"""Đơn sỉ web đi giao: mỗi đơn đúng một vận đơn, địa chỉ quán lưu một lần.

Anh Việt 27/12/2026: "Xem phần đơn sỉ không qua vận đơn". Trước bản này đơn sỉ không tạo
vận đơn ở bước nào và không chỗ nào hỏi địa chỉ giao, nên Sales không phân công được.

Luật:
1. Đơn đã chốt ngày giao và đủ điều kiện tiền (công nợ, hoặc trả trước đã chuyển đủ) thì máy
   lập một vận đơn gắn phiếu đặt (ô don_si, duy nhất). Dời ngày thì vận đơn đổi ngày, huỷ đơn
   thì vận đơn huỷ. Vận đơn Sales tự huỷ thì máy không tự mở lại, bấm Phân công mới mở lại.
   Đơn mất điều kiện giữa chừng (dời sang ngày khách chưa đồng ý, phiếu thu bị huỷ) thì vận đơn
   tạm dừng: không ai phân công hay giao được, đủ điều kiện lại thì máy tự mở, phân công lại.
2. Địa chỉ nằm trong Sổ địa chỉ khách có sẵn, chép vào từng đơn lúc đặt. Đơn chưa có địa chỉ
   vẫn có vận đơn, màn chỉ nhắc.
3. Vận đơn chỉ lo việc giao: không thu hộ, không lập phiếu giao hàng, không xuất hoá đơn. Hai
   việc đó vẫn do người bấm trong đơn, ở màn Đơn hàng (banh_si.giao_hang).
"""

import json
import re

SO = "Sales Order"
VD = "Van Don"
DC_TOI_THIEU, DC_TOI_DA = 8, 500
DUONG_TOI_THIEU = 4  # v1188: đã chọn phường riêng thì ô còn lại chỉ là số nhà, tên đường ("5 D2")
# Vận đơn tạm dừng là vận đơn Huỷ mang đúng lý do này, để mọi cửa giao hàng có sẵn đều chặn;
# phân biệt với vận đơn Sales tự huỷ (máy không mở lại).
TAM_DUNG = "Tạm dừng: đơn sỉ chưa đủ điều kiện giao"
O_GIAO = ("dia_chi", "nguoi_nhan", "sdt_nhan", "ghi_chu", "phuong", "lat", "lng")


# ---------------------------------------------------------------- phép thuần

def _gon(s, dai):
	return re.sub(r"\s+", " ", str(s or "")).strip()[:dai]


def chuan_giao(raw):
	"""Nơi giao khách sỉ gửi kèm đơn -> {dia_chi, nguoi_nhan, sdt_nhan}. Rỗng là khách không gửi
	(trang cũ còn mở): lấy theo sổ địa chỉ. v1188: có mã phường (ô Phường giao) thì ghép tên phường vào
	địa chỉ bằng đúng hàm của trang đặt bánh và trả thêm `phuong`; mã lạ thì bỏ qua. THUẦN."""
	from vagabond import phuong_giao

	if not isinstance(raw, dict):
		return {}
	dc = _gon(raw.get("dia_chi"), DC_TOI_DA + 1)
	if not dc:
		return {}
	p = phuong_giao.tim(raw.get("phuong"))
	du = len(dc) >= (DUONG_TOI_THIEU if p else DC_TOI_THIEU)
	dc = phuong_giao.dia_chi_co_phuong(dc, p)
	if not du or len(dc) > DC_TOI_DA:
		raise ValueError("Điền địa chỉ giao đủ số nhà, tên đường, phường.")
	sdt = re.sub(r"[\s.()+-]", "", str(raw.get("sdt_nhan") or ""))
	if sdt.startswith("84"):
		sdt = "0" + sdt[2:]
	if sdt and not re.fullmatch(r"0\d{8,10}", sdt):
		raise ValueError("Số điện thoại người nhận chưa đúng.")
	return dict({"dia_chi": dc, "nguoi_nhan": _gon(raw.get("nguoi_nhan"), 140), "sdt_nhan": sdt}, **({"phuong": p["ten"]} if p else {}))


def can_van_don(lich, trang_thai):
	"""Đơn này tới lúc lập vận đơn chưa. THUẦN."""
	return lich == "da_chot" and trang_thai == "cho_giao"


def duoc_giao(lich, trang_thai):
	"""Đơn còn được chở đi không. Hoá đơn xuất lúc bánh rời kho nên đơn có hoá đơn vẫn có thể đang
	trên đường. THUẦN."""
	return can_van_don(lich, trang_thai) or (lich == "da_chot" and trang_thai == "da_giao")


def nhac_xe_cu(kenh, ma_chuyen):
	"""Mở lại vận đơn đã từng gọi xe: huỷ vận đơn trên app không huỷ chuyến bên hãng, mà mã chuyến sắp gỡ khỏi vận đơn, nên
	phải nói ngay cho người bấm. Dùng chung đơn sỉ, đơn event. THUẦN."""
	return "Vận đơn cũ đã gọi xe %s, chuyến %s. Huỷ chuyến đó trên ứng dụng của hãng trước khi gọi xe mới." % (kenh or "của hãng", ma_chuyen) if ma_chuyen else ""


def viec_dong_bo(t, vd):
	"""Máy phải làm gì với vận đơn của một đơn sỉ: "lap", "huy", "dung", "mo_lai", "ngay" hoặc rỗng. THUẦN.

	t: {lich, trang_thai, ngay_hen}; vd: {trang_thai, ngay_giao, ly_do_loi} hoặc None."""
	if not vd:
		return "lap" if can_van_don(t.get("lich"), t.get("trang_thai")) else ""
	duoc = duoc_giao(t.get("lich"), t.get("trang_thai"))
	if vd.get("trang_thai") == "Huỷ" and vd.get("ly_do_loi") == TAM_DUNG and duoc:
		return "mo_lai"
	if vd.get("trang_thai") in ("Đã giao", "Huỷ"):
		return ""
	if t.get("trang_thai") == "da_huy":
		return "huy"
	if not duoc:
		return "dung"
	ngay = str(t.get("ngay_hen") or "")[:10]
	return "ngay" if ngay and ngay != str(vd.get("ngay_giao") or "")[:10] else ""


# ---------------------------------------------------------------- chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, nowdate  # noqa: E402


def _bs():
	from vagabond import banh_si

	return banh_si


def _van_don(so_name, khoa=False):
	return frappe.db.get_value(VD, {"don_si": so_name}, ["name", "trang_thai", "ngay_giao", "booking_id", "chuyen",
		"shipper", "kenh", "ly_do_loi"], as_dict=True, for_update=khoa)


def _trong_so(khach):
	from vagabond import hop_thu_don

	return next(iter(hop_thu_don.so_dia_chi_cua(khach)), None) or {}


def giao_mac_dinh(khach):
	"""Địa chỉ điền sẵn ở trang đặt sỉ: địa chỉ mặc định trong sổ, không có thì dòng dùng gần nhất.
	v1188: kèm phần tách sẵn cho hai ô của trang (duong, phuong_ma); dia_chi vẫn là cả dòng đã lưu."""
	from vagabond import phuong_giao

	a = _trong_so(khach)
	duong, ma = phuong_giao.tach_dia_chi(a.get("dia_chi"))
	return dict({k: a.get(k) or "" for k in ("dia_chi", "nguoi_nhan", "sdt_nhan")}, duong=duong, phuong_ma=ma)


def giao_cua_don(khach, du_lieu):
	"""Nơi giao của một đơn: bản chép trong đơn, đơn chưa có thì theo sổ địa chỉ của quán."""
	g = (du_lieu or {}).get("giao") or {}
	if not g.get("dia_chi"):
		g = _trong_so(khach)
	return {k: g.get(k) or "" for k in O_GIAO}


def _dong_trong_so(khach, dia_chi, them=()):
	"""Dòng trong Sổ địa chỉ của quán cùng địa chỉ này, không có thì None. Một nơi so cho lưu và báo phí."""
	from vagabond.so_dia_chi import DT_DC, khoa_dia_chi

	k = khoa_dia_chi(dia_chi)
	return next((x for x in frappe.get_all(DT_DC, filters={"khach": khach}, fields=["name", "dia_chi"] + list(them),
		limit_page_length=0) if khoa_dia_chi(x.dia_chi) == k), None)


def noi_bao_phi(khach, giao):
	"""{dia_chi, lat, lng} để hỏi phí giao: địa chỉ đã có trong sổ thì kèm toạ độ đã lưu."""
	dc = (giao or {}).get("dia_chi") or ""
	if not dc:
		return {}
	cu = {} if flt(giao.get("lat")) else (_dong_trong_so(khach, dc, ("lat", "lng")) or {})
	return {"dia_chi": dc, "lat": flt(giao.get("lat") or cu.get("lat")), "lng": flt(giao.get("lng") or cu.get("lng"))}


def nho_dia_chi(khach, giao):
	"""Nơi giao quán vừa điền thành địa chỉ mặc định, lần đặt sau tự điền. Trả dòng trong sổ."""
	from vagabond.so_dia_chi import DT_DC, tach_phuong

	if not (giao or {}).get("dia_chi"):
		return {}
	cu = _dong_trong_so(khach, giao["dia_chi"])
	if cu:
		d = frappe.get_doc(DT_DC, cu.name)
	else:
		phuong, tinh = tach_phuong(giao["dia_chi"])
		d = frappe.get_doc({"doctype": DT_DC, "khach": khach, "ten_goi": "Địa chỉ giao", "dia_chi": giao["dia_chi"],
			"phuong": phuong, "tinh": tinh, "nguon": "Đơn sỉ web"})
	for o in ("nguoi_nhan", "sdt_nhan"):
		# Ô này điền sẵn trên trang đặt: quán xoá trắng là đã đổi ý, không giữ người nhận cũ.
		d.set(o, giao.get(o) or "")
	if giao.get("phuong"):
		d.phuong = giao["phuong"]
	d.so_lan = cint(d.get("so_lan")) + 1
	d.lan_cuoi = nowdate()
	d.mac_dinh = 1
	d.flags.ignore_permissions = True
	if cu:
		d.save()
	else:
		d.insert()
	frappe.db.sql("update `tab%s` set mac_dinh = 0 where khach = %%s and name != %%s" % DT_DC, (khach, d.name))
	return d


def _o_noi_giao(khach, giao, du_lieu):
	"""Các ô nơi giao của vận đơn. Người giao gọi số người nhận; chưa có thì gọi người đã đặt đơn này
	(quán có nhiều người đặt, banh_si ghi vào đơn), sau cùng là số chính của quán."""
	sdt = giao.get("sdt_nhan") or (du_lieu.get("nguoi_dat") or {}).get("sdt") or frappe.db.get_value("Customer", khach, "vgb_si_sdt") or ""
	return {"dia_chi": giao.get("dia_chi") or "", "phuong": giao.get("phuong") or "", "lat": flt(giao.get("lat")),
		"lng": flt(giao.get("lng")), "sdt": sdt, "nguoi_nhan": giao.get("nguoi_nhan") or "",
		"sdt_nhan": giao.get("sdt_nhan") or ""}


def _du_lieu(so_name):
	return json.loads(frappe.db.get_value(SO, so_name, "vgb_si_du_lieu") or "{}")


def _ghi_chu(t, giao):
	return "\n".join(x for x in ("Đơn sỉ web %s" % t["ma"], t.get("ghi_chu"), giao.get("ghi_chu")) if x)


def _lap(t):
	from vagabond import van_don

	dl = _du_lieu(t["name"])
	giao = giao_cua_don(t["ma_khach"], dl)
	doc = frappe.get_doc(dict(_o_noi_giao(t["ma_khach"], giao, dl), doctype=VD, don_si=t["name"], ma_don=t["ma"],
		khach=t["khach"], ngay_giao=t["ngay_hen"], kenh="Shipper nội bộ", trang_thai="Chờ giao", tien_thu_ho=0,
		ghi_chu=_ghi_chu(t, giao)))
	doc.insert(ignore_permissions=True)
	van_don._ghi_mon(doc.name, [{"ma_hang": d["ma"], "ten": d["ten"], "so_luong": d["sl"]} for d in t["dong"]])
	return doc.name


def dong_bo(so_name, mo_lai=0):
	"""Đưa vận đơn của MỘT đơn sỉ về đúng tình trạng đơn. Bên gọi đã khoá phiếu đặt.
	Trả {name, viec, nhac}: nhac là việc người phải làm tay (xe hãng đã gọi thì máy không huỷ hộ)."""
	t = _bs().tom_tat(so_name, khoa=True)
	vd = _van_don(so_name, khoa=True)
	viec, nhac = viec_dong_bo(t, vd), ""
	if viec == "lap":
		return {"name": _lap(t), "viec": viec, "nhac": ""}
	if not vd:
		return {"name": "", "viec": "", "nhac": ""}
	if mo_lai and vd.trang_thai == "Huỷ" and duoc_giao(t["lich"], t["trang_thai"]):
		viec = "mo_lai"
	if viec in ("huy", "dung"):
		frappe.db.set_value(VD, vd.name, {"trang_thai": "Huỷ", "chuyen": "", "thu_tu": 0,
			"ly_do_loi": TAM_DUNG if viec == "dung" else "Đơn sỉ đã huỷ"})
	elif viec == "ngay":
		# Chuyến và xếp tuyến theo ngày nên phải gỡ. Người giao giữ nguyên: màn tự hiện dấu Đổi
		# ngày so với lúc phân công để Sales báo lại (chong_nham).
		frappe.db.set_value(VD, vd.name, {"ngay_giao": t["ngay_hen"], "chuyen": "", "thu_tu": 0})
	elif viec == "mo_lai":
		if vd.booking_id:
			# Mã chuyến cũ còn trên vận đơn thì không gọi xe mới được; giữ dấu vết ở ghi chú của vận đơn.
			frappe.get_doc(VD, vd.name).add_comment("Comment", "Mở lại vận đơn, gỡ chuyến %s cũ %s." % (vd.kenh or "", vd.booking_id))
		frappe.db.set_value(VD, vd.name, {"trang_thai": "Chờ giao", "ngay_giao": t["ngay_hen"], "shipper": None,
			"kenh": "Shipper nội bộ", "chuyen": "", "thu_tu": 0, "ly_do_loi": "", "ban_chup": "", "booking_id": "", "tracking_url": ""})
		nhac = nhac_xe_cu(vd.kenh, vd.booking_id)
	if viec in ("huy", "dung", "ngay") and vd.booking_id:
		nhac = "Đã gọi xe %s cho đơn này, đổi hoặc huỷ chuyến trên ứng dụng của hãng." % (vd.kenh or "")
	elif viec in ("huy", "dung") and vd.shipper:
		nhac = "Đơn đã rút khỏi danh sách của %s, báo lại để dừng giao." % (_ten_nguoi(vd.shipper) or "người giao")
	return {"name": vd.name, "viec": viec, "nhac": nhac}


def dong_bo_kem(so_name):
	"""dong_bo chạy kèm thao tác khác (chốt ngày, huỷ đơn, tiền về). Hỏng thì lùi riêng phần vận đơn,
	thao tác chính vẫn xong, nhịp 5 phút làm lại. Trả câu nhắc cho người bấm."""
	moc = "bsi_vd_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(moc)
	try:
		return dong_bo(so_name)["nhac"]
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point=moc)
		frappe.log_error(title="Đơn sỉ: đồng bộ vận đơn %s" % so_name, message=frappe.get_traceback())
		return ""


def _khong_thi_noi(t):
	"""Vì sao đơn chưa phân công được, nói đúng việc phải làm trước."""
	if t["trang_thai"] in ("da_giao", "da_huy"):
		return "Đơn %s đã %s." % (t["ma"], t["nhan"].lower())
	if t["lich"] == "cho_khach":
		return "Đơn %s đang chờ khách đồng ý ngày giao mới. Khách đồng ý thì đơn tự vào danh sách giao." % t["ma"]
	if t["lich"] != "da_chot":
		return "Đơn %s chưa chốt ngày giao. Mở đơn, bấm Chốt ngày giao rồi phân công." % t["ma"]
	return "Đơn %s trả trước, chưa nhận đủ tiền. Tiền về thì đơn tự vào danh sách giao." % t["ma"]


@frappe.whitelist(methods=["POST"])
def lap(name):
	"""Màn Đơn hàng bấm Phân công khi đơn chưa có vận đơn (hoặc vận đơn Sales đã huỷ)."""
	bs = _bs()
	bs._kiem_quyen_sales()
	bs._khoa_don(name)
	r = dong_bo(name, mo_lai=1)
	if not r["name"] or frappe.db.get_value(VD, r["name"], "trang_thai") == "Huỷ":
		frappe.throw(_khong_thi_noi(bs.tom_tat(name)))
	frappe.db.commit()
	return r


@frappe.whitelist(methods=["POST"])
def dat_dia_chi(name, ma_dia_chi):
	"""Sales chọn nơi giao của đơn từ Sổ địa chỉ của quán (thêm, sửa ở chính sổ đó)."""
	from vagabond.so_dia_chi import DT_DC

	bs = _bs()
	bs._kiem_quyen_sales()
	bs._khoa_don(name)
	t = bs.tom_tat(name, khoa=True)
	if t["trang_thai"] == "da_huy":
		frappe.throw("Đơn %s đã huỷ." % t["ma"])
	a = frappe.db.get_value(DT_DC, ma_dia_chi, ["khach"] + list(O_GIAO), as_dict=True)
	if not a or a.khach != t["ma_khach"]:
		frappe.throw("Địa chỉ không thuộc quán của đơn này.")
	vd = _van_don(name, khoa=True)
	if vd and vd.trang_thai == "Đã giao":
		frappe.throw("Đơn %s đã giao, không đổi địa chỉ." % t["ma"])
	giao = {k: a.get(k) or "" for k in O_GIAO}
	dl = _du_lieu(name)
	frappe.db.set_value(SO, name, "vgb_si_du_lieu", json.dumps(dict(dl, giao=giao), ensure_ascii=False), update_modified=False)
	nhac = ""
	if vd:
		frappe.db.set_value(VD, vd.name, dict(_o_noi_giao(t["ma_khach"], giao, dl), ghi_chu=_ghi_chu(t, giao)))
		if vd.booking_id:
			nhac = "Đã gọi xe %s tới địa chỉ cũ, sửa điểm giao trên ứng dụng của hãng." % (vd.kenh or "")
	if t["phi_tt"] in ("co_phi", "chua_ro") and t["trang_thai"] != "da_giao":
		nhac = (nhac + " " if nhac else "") + "Phí giao chưa đổi theo địa chỉ mới, bấm Phí giao để tra lại."
	frappe.db.commit()
	return {"ok": 1, "nhac": nhac}


def _ten_nguoi(user):
	return (frappe.db.get_value("User", user, "full_name") if user else "") or ""


def chua_toi(ds_so):
	"""Trong các đơn đã có hoá đơn, đơn nào vận đơn bị huỷ nên bánh chưa tới quán. Đơn xuất hoá đơn từ
	trước khi có vận đơn sỉ thì không có vận đơn nào, vẫn là xong."""
	return set(frappe.get_all(VD, filters={"don_si": ["in", list(ds_so)], "trang_thai": "Huỷ"}, pluck="don_si",
		limit_page_length=0)) if ds_so else set()


def cua_don(so_name):
	"""Vận đơn của đơn cho màn Đơn sỉ web, rỗng nếu chưa có."""
	v = _van_don(so_name)
	if not v:
		return {}
	dung = v.trang_thai == "Huỷ" and v.ly_do_loi == TAM_DUNG
	return {"name": v.name, "trang_thai": v.trang_thai, "nhan": "Tạm dừng tới khi đơn đủ điều kiện giao" if dung else v.trang_thai,
		"nguoi_giao": "" if dung else _ten_nguoi(v.shipper)}


def quet():
	"""Nhịp 5 phút (gọi từ banh_si.quet): tiền về, phiếu đặt bị huỷ trên Desk, đơn có từ trước bản này."""
	bs = _bs()
	con = set(bs.don_mo_si())
	co_vd = frappe.get_all(VD, filters={"don_si": ["is", "set"], "trang_thai": ["not in", ["Đã giao", "Huỷ"]]},
		pluck="don_si", limit_page_length=0)
	for ten in sorted(con | set(co_vd)):
		try:
			bs._khoa_don(ten)
			dong_bo(ten)
			frappe.db.commit()
		except Exception as e:
			frappe.db.rollback()
			from vagabond.loi_csdl import chet_giao_dich

			if not chet_giao_dich(e):
				frappe.log_error(title="Đơn sỉ: đồng bộ vận đơn %s" % ten, message=frappe.get_traceback())
