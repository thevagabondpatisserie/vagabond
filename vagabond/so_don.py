# -*- coding: utf-8 -*-
"""v745 Quản lý đơn hàng đặt trước (Sổ đơn của điểm bán), phần chạm hệ.

Đọc mục đích, nguồn và luật gộp ở đầu so_don_thuan.py. Màn chỉ đọc, không ghi
đơn nào. Hai việc ghi duy nhất:
  - luu_diem_giao_web: ô Cài đặt "điểm làm đơn web giao tận nơi" (quản lý);
  - dong_bo_xa: lịch 30 phút kéo đơn Pancake từ ngày kia tới 30 ngày tới về
    Van Don (cùng đường van_don._dong_bo_pancake), để đơn Sales lên tay trên
    Pancake cho ngày xa cũng hiện, không chờ ai mở Vận đơn bấm Đồng bộ.
"""

import json

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import chong_nham, cua_don, ghi_chu_don, hoi_truoc_giao_thuan
from vagabond import so_don_thuan as t

QUYEN = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng",
	"Accounts User", "Accounts Manager", "Giám đốc")
QUYEN_CAI = ("System Manager", "Giám đốc", "Sales Manager")
# Ô Cài đặt đọc thẳng bảng Singles (lib.cfg_o), không cần thêm cột doctype.
O_DIEM_GIAO_WEB = "vgb_so_don_diem_giao_web"
# Mốc bắt đầu gắn nhãn Chưa xem, bản vá v1186_moc_don_moi ghi một lần: đơn lên trước bản này không bỗng dưng thành Chưa xem.
O_MOC_DON_MOI = "vgb_moc_don_moi"
# Anh Việt chốt 08/12/2026: đơn web giao tận nơi mặc định tính cho 9 Trần Cao Vân
# (District 1). Ô chưa từng lưu thì dùng mặc định này; "Chưa chọn" lưu dấu KHONG_CHON
# để phân biệt với ô trống (cfg_o trả chuỗi rỗng cho cả hai).
DIEM_GIAO_WEB_MAC_DINH = "TCV"
KHONG_CHON = "-"
# Kéo đơn xa: ngày bắt đầu (sau hôm nay) và số ngày, chia khúc 7 ngày cho
# mỗi lần gọi Pancake nằm gọn trong trần 10 trang x 100 đơn.
XA_TU = 2
XA_DEN = 30
XA_KHUC = 7


def _co_quyen(ds):
	return bool(set(ds) & set(frappe.get_roles()))


def _kiem_quyen():
	if not _co_quyen(QUYEN):
		frappe.throw("Màn Đơn hàng Madeleine mở cho Sales, quản lý cửa hàng, kế toán và giám đốc.",
			frappe.PermissionError)


def _ngay(a, n):
	return str(add_days(a, n))[:10]


def _ds_diem():
	"""Mọi điểm bán kèm nhãn pickup (cùng nguồn diem_ban, pickup). Lấy cả điểm
	đã tắt: đơn đặt trước của điểm vừa đóng vẫn phải hiện (thu_diem_ban_689)."""
	from vagabond import diem_ban, pickup

	ds = diem_ban.ds()
	nhan = {x["ma"]: x for x in pickup.tu_ds(ds)}
	ra = []
	for d in ds:
		p = nhan.get(d["ma"]) or {}
		ra.append({"ma": d["ma"], "ten": d.get("ten") or d["ma"], "ten_ngan": d.get("ten_ngan") or "",
			"ngan": p.get("ngan") or "", "nhan": p.get("nhan") or "", "dia_chi": d.get("dia_chi") or p.get("dia_chi") or ""})
	return ra


def diem_giao_web():
	from vagabond.lib import cfg_o

	return t.chot_diem_giao_web(cfg_o(O_DIEM_GIAO_WEB), DIEM_GIAO_WEB_MAC_DINH, KHONG_CHON)


# ---------------------------------------------------------------- đọc nguồn

def _doc_chat(tu, den, ds_diem, pids=None):
	"""Đơn đã lên từ Chat tư vấn khách. Ngày nhận nằm trong du_lieu nên đọc các
	đơn gửi trong 120 ngày qua rồi lọc theo ngày nhận.

	pids: đọc đúng các đơn có mã Pancake này, mọi ngày (đơn đã dời lịch trên
	Pancake vào khoảng đang xem; ngày hiện hành chốt ở chot_ngay)."""
	from vagabond.hop_thu_don import DT

	ma_diem = {d["ma"] for d in ds_diem}
	loc = {"trang_thai": ["in", ["Đã lên đơn", "Đang gửi"]]}
	if pids is None:
		loc["modified"] = [">=", _ngay(tu, -120)]
	else:
		loc["don_pancake"] = ["in", list(pids)]
	ra = []
	for d in frappe.get_all(DT, filters=loc,
			fields=["name", "creation", "trang_thai", "tong", "ma_don", "don_pancake", "du_lieu", "hoi_thoai", "phieu_dat", "huy_luc"],
			limit_page_length=0):
		try:
			p = json.loads(d.du_lieu or "{}")
		except ValueError:
			continue
		ngay = str(p.get("ngay") or "")[:10]
		if pids is None and not t.trong_khoang(ngay, tu, den):
			continue
		ch = str(p.get("cua_hang") or "").strip().upper()
		r = t.dong("chat" if d.hoi_thoai else "tay", d.ma_don or d.name, ngay, p.get("ten"), p.get("mon"), diem=ch if ch in ma_diem else "",
			gio=t.gio_tu_khung(p.get("khung_gio")), tu_lay=p.get("tai_quay"), mo=d.hoi_thoai or "", sdt=p.get("sdt"),
			dia_chi="" if p.get("tai_quay") else p.get("dia_chi"), pancake_id=d.don_pancake, tien=d.tong,
			ghi_chu=p.get("ghi_chu"), thu=d.tong if p.get("thanh_toan") == "tien_mat" else 0,
			loi_chuc=p.get("loi_chuc"), sales=p.get("sales"))
		# BL-14: Pancake báo huỷ ghi dấu ở huy_luc (huy_don_chat), kể cả khi chưa có Van Don.
		r["tao"] = str(d.get("creation") or "")[:16]
		r.update({"_d_tt": d.trang_thai, "_pt": p.get("thanh_toan") or "", "_huy": 1 if d.get("huy_luc") else 0})
		if d.get("phieu_dat"):
			r["_so"] = d.phieu_dat
			# v828 (anh Việt 15/12/2026): chỉ đơn chat lên thẳng ERP sửa được trên màn này, qua
			# đúng đường Sửa đơn của Chat tư vấn (sua_don, kiểm khoá lại ở máy chủ). Đơn Pancake sửa trên Pancake.
			r["sua"] = d.name
		ra.append(r)
	return _ap_phieu_dat(ra)


def _ap_phieu_dat(ra):
	"""Dòng chat lên thẳng ERP (mã CHT): tiền, trạng thái theo phiếu đặt."""
	ds = sorted({r["_so"] for r in ra if r.get("_so")})
	if not ds:
		return ra
	from vagabond import don_chat_erp

	giao = {s.name: flt(s.per_billed) >= 100 or s.status == "Completed" for s in frappe.get_all(don_chat_erp.SO,
		filters={"name": ["in", ds]}, fields=["name", "per_billed", "status"], limit_page_length=0)}
	for r in ra:
		so = r.pop("_so", None)
		if so:
			r["so"] = so
			tien = don_chat_erp.tom_tat(so)
			t.ap_phieu_dat(r, tien, giao.get(so, False), bool(tien) and tien.get("cach") == don_chat_erp.PT_TM)
	return ra


def _doc_web(tu, den, ds_diem, pids=None):
	"""Đơn trang đặt bánh (Don Web không phải WEBORDER), theo ngày nhận.
	pids: như _doc_chat, đọc theo mã Pancake mọi ngày."""
	from vagabond import thu_ho_quay as thq
	from vagabond.don_quay import KENH

	mac_dinh = diem_giao_web()
	ma_diem = {d["ma"] for d in ds_diem}
	loc = ({"ngay_nhan": ["between", [tu + " 00:00:00", den + " 23:59:59"]]} if pids is None
		else {"pancake_id": ["in", list(pids)]})
	ra = []
	for d in frappe.get_all("Vagabond Don Web", filters=loc,
			fields=["name", "creation", "trang_thai", "ho_ten", "dien_thoai", "ngay_nhan", "tu_lay", "thanh_toan", "tien_banh",
				"snapshot", "pancake_id", "pancake_display_id", "vgb_kenh", "vgb_tt_trang_thai"] + list(thq.TRUONG_TT),
			limit_page_length=0):
		if (d.get("vgb_kenh") or "") == KENH:
			continue
		# v801: quầy đã thu hộ thì đơn đã trả đủ: không còn tiền thu khi giao.
		thu_tt = thq.tt_thu_gop(d)
		try:
			sn = json.loads(d.snapshot or "{}")
		except ValueError:
			sn = {}
		if d.tu_lay:
			diem = t.diem_theo_ten(sn.get("diem_lay_ten"), ds_diem) or t.diem_theo_dia_chi(sn.get("dia_chi"), ds_diem)
		else:
			diem = mac_dinh if mac_dinh in ma_diem else ""
		r = t.dong("web", d.pancake_display_id or d.name, str(d.ngay_nhan), d.ho_ten, sn.get("mon"), diem=diem,
			gio=t.gio_tu_datetime(d.ngay_nhan), tu_lay=d.tu_lay, mo=d.name, sdt=d.dien_thoai,
			dia_chi="" if d.tu_lay else sn.get("dia_chi"), pancake_id=d.pancake_id, tien=d.tien_banh,
			ghi_chu=sn.get("ghi_chu_in"), loi_chuc=sn.get("ghi_chu_in"),
			thu=d.tien_banh if str(d.thanh_toan or "").strip().lower() == "cash" and thu_tt != "Da thu" else 0)
		r["ma_goc"], r["tao"] = [("Mã web", d.name)], str(d.get("creation") or "")[:16]
		r.update({"_web_tt": d.trang_thai, "_thu": thu_tt, "_pt": d.thanh_toan or sn.get("thanh_toan") or ""})
		ra.append(r)
	return ra


def _doc_quay(tu, den):
	"""Đơn web Tại quầy (giao ngay): ngày nhận là ngày đặt; bỏ đơn chưa trả tiền
	(chưa vào quầy, đúng như màn Đơn giao của quầy)."""
	from vagabond import don_quay

	ra = []
	for d in frappe.get_all("Vagabond Don Web", filters={"vgb_kenh": don_quay.KENH,
			"creation": ["between", [tu + " 00:00:00", den + " 23:59:59"]], "vgb_tt_quay": ["!=", don_quay.TT_CHO_TRA]},
			fields=["name", "creation", "ho_ten", "dien_thoai", "tu_lay", "tien_banh", "snapshot", "vgb_tt_quay", "vgb_diem"],
			limit_page_length=0):
		sn = don_quay._snap(d)
		mon = [{"ma": x.get("ma"), "ten": x.get("ten"), "sl": x.get("sl")} for x in don_quay.mon_tu_snapshot(sn)]
		tt = t.TT_QUAY.get(d.vgb_tt_quay or "", "cho_giao")
		ra.append(t.dong("quay", d.name, str(d.creation), d.ho_ten, mon, diem=(d.vgb_diem or "").upper(),
			gio=t.gio_tu_datetime(d.creation), tt=tt, nhan_tt=d.vgb_tt_quay, tu_lay=d.tu_lay, mo=d.name,
			sdt=d.dien_thoai, dia_chi="" if d.tu_lay else sn.get("dia_chi"), tien=d.tien_banh, thu=0) | {"tao": str(d.creation or "")[:16]})
	return ra


def _doc_van_don(tu, den, ds_diem, loc=None):
	"""Van Don của khách trong khoảng; vận đơn kho cũ không hiện ở màn của Sales (v1102).
	Mỗi bản mang sẵn dòng nguồn Pancake để gop_van_don dùng khi không thuộc đơn chat,
	web nào, và khối vận đơn `vdo` để màn làm việc giao hàng."""
	from vagabond import van_don

	ds = frappe.get_all("Van Don", filters=van_don.loc_don_khach(loc or {"ngay_giao": ["between", [tu, den]]}),
		fields=sorted(set(t.O_VAN_DON) | {"creation", "khach", "sdt", "ngay_giao", "gio_giao", "tag_gio", "ghi_chu", "pancake_id",
			"ghi_chu_in", "ban_chup", "don_si", "don_event", "nguoi_nhan", "sdt_nhan"} | set(hoi_truoc_giao_thuan.O_KEM)), limit_page_length=0)
	mon = {}
	if ds:
		for m in frappe.get_all("Van Don Mon", filters={"parent": ["in", [d.name for d in ds]]},
				fields=["parent", "ma_hang", "ten", "so_luong"], order_by="parent asc, idx asc", limit_page_length=0):
			mon.setdefault(m.parent, []).append({"ma": m.ma_hang, "ten": m.ten, "sl": m.so_luong})
	ra, ten = [], {x["ma"]: x["ten_ngan"] or x["ten"] for x in ds_diem}
	for d in ds:
		if d.don_si:
			ra.append({"name": d.name, "don_si": d.don_si, "dong": _dong_vd_si(d, mon.get(d.name))})
			continue
		if d.don_event:
			ra.append({"name": d.name, "don_event": d.don_event, "dong": _dong_vd_si(d, mon.get(d.name), "event", d.don_event),
				"goc": d, "mon": mon.get(d.name)})
			continue
		tu_lay = t.hen_tu_lay(d)
		diem = (d.diem_pickup or "").upper() or t.diem_cua_don(d, ds_diem)
		g = t.tt_van_don(d.trang_thai) or "cho_giao"
		dong = t.dong("tay" if cua_don.la_ma(d.pancake_id) else "pancake", d.ma_don or d.name, d.ngay_giao, d.khach, mon.get(d.name), diem=diem,
			gio=_gio_vd(d), tt=g, nhan_tt=d.trang_thai, tu_lay=tu_lay, mo=d.name,
			sdt=d.sdt, dia_chi="" if tu_lay else d.dia_chi, pancake_id=d.pancake_id, thu=d.tien_thu_ho,
			loi_chuc=d.ghi_chu_in)
		lech = t.lech_diem(d, ds_diem)
		dong.update({"vd": d.name, "vdo": dict(_khoi_vd(d, mon.get(d.name)), **({"lech_diem": {"ma": lech, "don": ten[lech], "gan": ten.get(d.diem_pickup.upper(), d.diem_pickup)}} if lech else {})), "_vao": str(d.creation or "")[:16]})
		ra.append({"name": d.name, "pancake_id": d.pancake_id, "trang_thai": d.trang_thai, "tien_thu_ho": d.tien_thu_ho,
			"dong": dong})
	return ra


def _khoi_vd(d, mon):
	"""Khối vận đơn kèm hai dấu so với bản chụp: đổi gì sau khi phân công hay in phiếu, hộp đã kiểm chưa."""
	v = t.khoi_van_don(d)
	xn = hoi_truoc_giao_thuan.kem_xn(d)
	if xn:
		v["xn"] = xn
	if d.get("ban_chup"):
		nay = chong_nham.chup(d, mon)
		tien = chong_nham.tien(d.ban_chup, d.tien_thu_ho)
		if tien and tien["tt"] == "cho":
			v["tien"] = tien
		doi, hop = chong_nham.doi(d.ban_chup, nay), chong_nham.hop(d.ban_chup, nay)
		if doi:
			v["doi"] = doi
		if hop:
			v["hop"] = hop
	return v


def _dong_vd_si(d, mon, nguon="si", mo=None):
	"""Vận đơn của đơn sỉ web, đơn event. Có quyền xem đơn gốc thì gop_si, gop_event ghép vào dòng đơn; không thì đứng riêng."""
	r = t.dong(nguon, d.ma_don or d.name, d.ngay_giao, d.khach, mon, gio=_gio_vd(d), tt=t.tt_van_don(d.trang_thai) or "cho_giao",
		nhan_tt=d.trang_thai, mo=mo or d.don_si, sdt=d.sdt, dia_chi=d.dia_chi)
	r.update({"vd": d.name, "vdo": _khoi_vd(d, mon)})
	return r


def _gio_vd(d):
	return d.tag_gio or t.gio_tu_datetime(d.gio_giao)


def _ngay_van_don(pids):
	"""{pancake_id: (ngày giao, giờ)} của Van Don hiện hành cho các đơn chat,
	web, MỌI ngày: Van Don là nơi Sales dời lịch (một nguồn ngày nhận)."""
	if not pids:
		return {}
	ra = {}
	for d in frappe.get_all("Van Don", filters={"pancake_id": ["in", list(pids)], "la_dieu_chuyen": ["in", [0, None]]},
			fields=["pancake_id", "ngay_giao", "tag_gio", "gio_giao"], order_by="modified desc", limit_page_length=0):
		pid = str(d.pancake_id or "")
		if pid and pid not in ra and d.ngay_giao:
			ra[pid] = (str(d.ngay_giao)[:10], _gio_vd(d))
	return ra


def _doc_tkr(tu, den, ds_diem):
	from vagabond import thiet_ke_rieng

	ra = []
	for r in thiet_ke_rieng.ds_don().get("rows") or []:
		if not t.trong_khoang(r.get("ngay"), tu, den):
			continue
		tt = t.TT_TKR.get(r.get("trang_thai"), "cho_giao")
		ten = " ".join(x for x in [r.get("tac_pham") or "Bánh thiết kế riêng", ("size " + r["kich_co"]) if r.get("kich_co") else ""] if x)
		ra.append(t.dong("dat_truoc", r.get("ma"), r.get("ngay"), r.get("khach"), [{"ma": "", "ten": ten, "sl": 1}],
			diem=t.diem_theo_ten(r.get("diem_nhan"), ds_diem), gio=r.get("gio") or "", tt=tt, nhan_tt=r.get("nhan"),
			tu_lay=1, mo=r.get("name"), sdt=r.get("sdt"), tien=r.get("tong"), thu=r.get("con_lai"),
			ghi_chu=r.get("ghi_chu")) | {"anh": r.get("anh") or "", "tao": str(r.get("dat_luc") or "")[:16]})
	return ra


def _doc_si(tu, den, ca_qua_han=False):
	"""ca_qua_han: màn mở mặc định thì đơn sỉ còn mở mà quá hạn trước khoảng đọc vẫn phải thấy (chip Đơn cũ chưa xong)."""
	from vagabond import banh_si
	from vagabond.si_van_don import can_van_don, chua_toi

	ra = []
	for r in banh_si.ds_don().get("rows") or []:
		# v770: đơn sỉ xếp theo ngày đang hẹn (ngày chốt, hoặc ngày khách muốn khi
		# chưa chốt) và ghi rõ trạng thái lịch khi chưa chốt.
		ngay = r.get("ngay_hen") or r.get("ngay")
		sot = ca_qua_han and ngay and str(ngay) < str(tu) and r.get("trang_thai") in ("cho_tt", "cho_giao")
		if not sot and not t.trong_khoang(ngay, tu, den):
			continue
		mon = [{"ma": x.get("ma"), "ten": x.get("ten"), "sl": x.get("sl")} for x in r.get("dong") or []]
		nhan = r.get("nhan") if r.get("lich", "da_chot") == "da_chot" else r.get("lich_nhan")
		ra.append(t.dong("si", r.get("ma"), ngay, r.get("khach"), mon, tt=t.TT_SI.get(r.get("trang_thai"), "cho_giao"),
			nhan_tt=nhan, mo=r.get("name"), tien=r.get("tong")))
		ra[-1]["tao"] = str(r.get("dat_luc") or "")[:16]
		# Chữ Công nợ và nút Chốt ngày giao trên thẻ đọc hai cờ này.
		ra[-1]["cong_no"] = 0 if r.get("tra_truoc") else 1
		ra[-1]["cho_xep"] = 1 if r.get("lich") == "cho_xep" and r.get("trang_thai") == "cho_giao" else 0
		ra[-1]["cho_phi"] = 1 if r.get("phi_tt") == "chua_ro" and r.get("trang_thai") in ("cho_tt", "cho_giao") else 0
		ra[-1]["phan_cong"] = 1 if can_van_don(r.get("lich"), r.get("trang_thai")) else 0
	# Hoá đơn xuất lúc bánh rời kho, vận đơn huỷ sau đó: bánh chưa tới quán, còn phải phân công lại.
	con = chua_toi([r["mo"] for r in ra if r["tt"] == "da_giao"])
	for r in ra:
		if r["mo"] in con:
			r.update({"chua_toi": 1, "phan_cong": 1})
	return ra


def _doc_event(tu, den, chi=None):
	"""Đơn event, tea break, bánh công ty đã lên (Hop Dong Ban Hang có ma_event). Vận đơn đọc theo đơn, không theo khoảng
	ngày: ngày giao của đơn event là nguồn duy nhất. Báo giá, hợp đồng chưa thành đơn thì không nằm ở đây.
	`chi`: chỉ đọc các đơn này (ca bench không đụng đơn thật)."""
	from vagabond import don_event as de, event_van_don

	ra = []
	loc = {"ma_event": ["is", "set"], "ngay_su_kien": ["between", [tu, den]]}
	if chi is not None:
		loc["name"] = ["in", list(chi)]
	ten = frappe.get_all(de.DT, filters=loc, pluck="name", limit_page_length=0)
	vd = _doc_van_don(tu, den, [], {"don_event": ["in", ten]}) if ten else []
	co, hom_nay = {v["don_event"]: v for v in vd}, nowdate()
	for n in ten:
		doc = frappe.get_doc(de.DT, n)
		ev = dict(de._tom_tat(doc, hom_nay), tao=str(doc.creation or ""))
		r = t.dong_event(ev, de._tien_don(doc), hom_nay, n in co)
		if n in co and event_van_don.lech(ev, co[n]["goc"], co[n]["mon"]):
			r["vd_lech"] = 1
		ra.append(r)
	return t.gop_event(ra, vd)


def _anh(rows):
	ma = sorted({m["ma"] for r in rows for m in r.get("mon") or [] if m.get("ma")})
	if not ma:
		return {}
	return {i.name: i.image for i in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"],
		limit_page_length=0, ignore_permissions=True) if i.image}


def _ten_sales(rows):
	"""Sales phụ trách và người giao lưu bằng tài khoản: đổi ra họ tên (không hiện địa chỉ email)."""
	giao = {(r.get("vdo") or {}).get("shipper") for r in rows}
	tk = sorted(({r["sales"] for r in rows if r.get("sales")} | giao) - {None, ""})
	ten = {}
	if tk:
		ten = {u.name: u.full_name for u in frappe.get_all("User", filters={"name": ["in", tk]},
			fields=["name", "full_name"], limit_page_length=0) if u.full_name}
	for r in rows:
		if r.get("sales"):
			r["sales"] = ten.get(r["sales"]) or r["sales"].split("@")[0]
		tk_giao = (r.get("vdo") or {}).get("shipper")
		if tk_giao:
			r["nguoi_giao"] = ten.get(tk_giao) or tk_giao.split("@")[0]


def _thu(ten, ham, an):
	"""Đọc một nguồn; thiếu quyền hay lỗi thì bỏ nguồn đó, ghi tên để màn báo,
	không làm hỏng cả màn."""
	try:
		return ham()
	except frappe.PermissionError:
		an.append({"nguon": ten, "ly_do": "thiếu quyền"})
	except Exception:
		frappe.log_error(frappe.get_traceback(), "so_don: đọc nguồn %s" % ten)
		an.append({"nguon": ten, "ly_do": "chưa đọc được"})
	return []


def _bo_thu_quay(rows):
	"""v1010: trừ khoản quầy đã thu hộ khỏi tiền cần thu của đơn chat, đơn web. Chạy TRƯỚC khi gộp Vận đơn:
	số trên Vận đơn đã trừ rồi, trừ nữa là mất phần khách còn nợ khi đơn tăng tiền."""
	from vagabond import thu_ho_quay

	quay = _thu("pancake", lambda: thu_ho_quay.da_thu_theo_don([r.get("pancake_id") for r in rows]), []) or {}
	for r in rows:
		k = quay.get(str(r.get("pancake_id") or "").upper())
		if k and r.get("thu"):
			r["thu"] = min(flt(r["thu"]), max(0, flt(r.get("tien")) - flt(k["moc"])))
	return rows


@frappe.whitelist()
def danh_sach(tu=None, den=None):
	"""Mọi đơn có ngày nhận trong khoảng, mọi nguồn, kèm điểm bán đã suy ra.
	Lọc điểm, nguồn, trạng thái, ngày làm ở màn (đếm chip khớp số dòng)."""
	from frappe.utils import now_datetime

	_kiem_quyen()
	hom_nay = nowdate()
	gio_nay = now_datetime()
	phut_nay = gio_nay.hour * 60 + gio_nay.minute
	mac_dinh = not tu and not den
	tu, den = t.chuan_khoang(tu, den, hom_nay, _ngay)
	ds_diem = _ds_diem()
	an = []
	goc = []
	goc += _thu("chat", lambda: _doc_chat(tu, den, ds_diem), an)
	goc += _thu("web", lambda: _doc_web(tu, den, ds_diem), an)
	vd = _thu("pancake", lambda: _doc_van_don(tu, den, ds_diem), an)
	# Ngày nhận hiện hành là ngày trên Van Don (Sales dời lịch ở Pancake). Đơn
	# chat, web có ngày gốc ngoài khoảng mà Van Don đã dời vào khoảng: đọc theo
	# mã Pancake. Rồi chốt ngày một lần, trước khi lọc khoảng và gộp.
	da_doc = {str(r.get("pancake_id")) for r in goc if r.get("pancake_id")}
	le = sorted({str(v.get("pancake_id")) for v in vd if v.get("pancake_id")} - da_doc)
	if le:
		goc += _thu("chat", lambda: _doc_chat(tu, den, ds_diem, pids=le), an)
		goc += _thu("web", lambda: _doc_web(tu, den, ds_diem, pids=le), an)
	ma_pc = sorted({str(r.get("pancake_id")) for r in goc if r.get("pancake_id")})
	ngay_vd = _thu("pancake", lambda: _ngay_van_don(ma_pc), an) or {}
	goc = t.chot_ngay(goc, ngay_vd, tu, den)
	vd_si = [v for v in vd if v.get("don_si")]
	rows = t.gop_van_don(_bo_thu_quay(goc), [v for v in vd if not v.get("don_si") and not v.get("don_event")])
	rows += _thu("quay", lambda: _doc_quay(tu, den), an)
	if _co_quyen(_quyen_tkr()):
		rows += _thu("dat_truoc", lambda: _doc_tkr(tu, den, ds_diem), an)
	si = _thu("si", lambda: _doc_si(tu, den, mac_dinh), an) if _co_quyen(_quyen_si()) else []
	cu = {r["mo"]: r["ngay"] for r in si if r["ngay"] < str(tu)}
	if cu:
		# Đơn sỉ quá hạn đứng ngoài khoảng: đọc đúng vận đơn của nó, không thì đơn đang giao hiện thành Cần phân công.
		vd_si += [v for v in _thu("pancake", lambda: _doc_van_don(min(cu.values()), tu, ds_diem), an) if v.get("don_si") in cu]
	rows += t.gop_si(si, vd_si)
	from vagabond import don_event

	rows += (_thu("event", lambda: _doc_event(tu, den), an) if don_event.xem_duoc()
		else t.gop_event([], [v for v in vd if v.get("don_event")]))
	rows = [t.chot_thu(r) for r in rows]
	for r in rows:
		r["tre"] = 1 if t.tre_giao(r, hom_nay) else 0
		r["nhom"] = t.nhom_viec(r)
		r["o"] = t.cac_o(r)
		gap = chong_nham.con_phut(r, hom_nay, phut_nay)
		if gap is not None:
			r["con_phut"] = gap
		quen = chong_nham.quen_giao(r, hom_nay, phut_nay)
		if quen:
			r["quen"] = quen
		doi = chong_nham.con_phut_tra(r, hom_nay, phut_nay)
		if doi is not None:
			r["con_phut_tra"] = doi
		# Đơn đã xong, đã huỷ thì thay đổi không còn ai phải báo.
		if r["nhom"] in ("xong", "huy") and r.get("vdo"):
			r["vdo"].pop("doi", None)
	chong_nham.dau_khach(rows)
	from vagabond import goi_y_giao, van_don

	if van_don._la_sales():
		# Gợi ý hỏng thì bảng phân công vẫn đủ như cũ, chỉ ghi Error Log.
		_thu("gợi ý người giao", lambda: goi_y_giao.gan(rows, hom_nay, phut_nay), [])
	_ten_sales(rows)
	_thu("khách cũ", lambda: _gan_khach_cu(rows), [])
	don_ve_erp = _gan_erp(rows)
	_gan_ma_nguon(rows)
	from vagabond.don_ve_erp import mon_bep_lam

	bep = _thu("mon", lambda: mon_bep_lam([m.get("ma") for r in rows for m in r["mon"]]), [])
	# Rỗng dạng dict là đọc được mà không có món bếp làm (cả khoảng ngày chỉ có dĩa, nĩa); _thu trả [] là đọc hỏng, khi đó không đoán.
	bep = bep if isinstance(bep, dict) else None
	anh = _anh(rows)
	for r in rows:
		r["mon"], so_banh = t.banh_truoc(r["mon"], bep or {})
		if not r.get("anh"):
			# Đơn có bánh thì ảnh đầu dòng phải là ảnh bánh, không lấy ảnh dĩa hay thiệp thay.
			r["anh"] = next((anh[m["ma"]] for m in r["mon"][:so_banh or None] if m.get("ma") in anh), "")
		# v1084: bảng xem đơn vẽ ảnh từng món (bánh, dĩa, nĩa, mua thêm), không chỉ ảnh đầu dòng.
		for m in r["mon"]:
			m["anh"] = anh.get(m.get("ma")) or ""
			if t.la_do_kem(m.get("ma"), bep):
				m["kem"] = 1
		# Đơn web: ghi chú và lời chúc cùng một ô, bản trên vận đơn là bản mới nhất nên không bày thêm bản lúc khách gửi.
		ghi, khac = r.pop("chu_ghi", ""), r.pop("chu_khac", "")
		r["gc"] = ghi_chu_don.ghep(r["mon"], ghi, "" if r["nguon"] == "web" and ghi else khac)
	_gan_tra_lai(rows)
	from vagabond import diem_ban

	cua_toi = diem_ban.diem_cua_nguoi(diem_ban.ds(), frappe.session.user)
	from vagabond import don_erp

	for r in rows:
		if cua_don.la_ma(r.get("pancake_id")):
			r["don_erp"] = r["pancake_id"]
	_gan_dat(rows)
	_thu("đơn mới", lambda: _gan_moi(rows, gio_nay), [])
	from vagabond import co_banh

	_thu("cờ bánh", lambda: co_banh.gan(rows), [])
	return {
		"len_don": 1 if cua_don.bat() and don_erp._duoc_ghi() else 0, "don_ve_erp": don_ve_erp, "rows": t.sap_xep(rows), "tu": tu, "den": den, "hom_nay": hom_nay,
		"cac_diem": [{"ma": d["ma"], "ten": d.get("ten_ngan") or d.get("ngan") or d["ten"]} for d in ds_diem],
		"diem_cua_toi": cua_toi[0] if cua_toi else "",
		"nguon": [{"k": k, "ten": v} for k, v in t.NGUON], "nhom": [{"k": k, "ten": v} for k, v in t.NHOM],
		"an": list({x["nguon"]: x for x in an}.values()), "diem_giao_web": diem_giao_web(), "sua_cai_dat": 1 if _co_quyen(QUYEN_CAI) else 0,
	}


def _gan_dat(rows):
	"""r["dat"]: lúc khách đặt, để xếp Khách mới đặt và hiện trên từng đơn. Đơn mã VGB lên tay lấy giờ của sổ đơn ERP.
	Đơn Pancake cũ không có giờ đặt thì lấy lúc đơn vào hệ thống, ghi dat_vao để màn nói đúng là giờ nào."""
	thieu = sorted({r["don_erp"] for r in rows if r.get("don_erp") and not r.get("tao")})
	gio = {d.name: str(d.creation)[:16] for d in frappe.get_all(cua_don.DT, filters={"name": ["in", thieu]},
		fields=["name", "creation"], limit_page_length=0)} if thieu else {}
	for r in rows:
		vao = r.pop("_vao", "")
		if not r.get("tao") and gio.get(r.get("don_erp")):
			r["tao"] = gio[r["don_erp"]]
		r["dat"] = r.get("tao") or vao
		if vao and not r.get("tao"):
			r["dat_vao"] = 1
		if t.trong_ngay(r):
			r["trong_ngay"] = 1


def moc_don_moi():
	"""Đơn lên từ lúc này mới gắn nhãn Chưa xem. Đọc thẳng bảng Singles: bản vá ghi mốc trước khi ô Cài đặt được dựng."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", ("Vagabond Settings", O_MOC_DON_MOI))
	return str(r[0][0] or "")[:16] if r else ""


def _gan_moi(rows, luc):
	"""Nhãn Chưa xem và ai mở đơn đầu tiên. Nguồn là View Log, chỉ do da_mo ghi. Chưa có mốc thì chưa gắn nhãn."""
	theo = {}
	for r in rows:
		r["xem"] = t.khoa_xem(r)
		for k in r["xem"]:
			theo[k.split(":", 1)[1]] = None
	if theo:
		for d in frappe.get_all("View Log", filters={"reference_doctype": ["in", list(t.XEM_DT.values())], "reference_name": ["in", list(theo)]},
				fields=["reference_name", "viewed_by", "creation"], order_by="creation asc", limit_page_length=0):
			theo[d.reference_name] = theo.get(d.reference_name) or d
	ten = {u.name: u.full_name for u in frappe.get_all("User", filters={"name": ["in", sorted({d.viewed_by for d in theo.values() if d})]},
		fields=["name", "full_name"], limit_page_length=0)}
	moc = moc_don_moi()
	tu = max(moc, str(add_days(luc, -t.MOI_NGAY))[:16])
	for r in rows:
		co = sorted((theo[k.split(":", 1)[1]] for k in r["xem"] if theo.get(k.split(":", 1)[1])), key=lambda d: d.creation)
		if co:
			r["mo_dau"] = {"ten": ten.get(co[0].viewed_by) or str(co[0].viewed_by).split("@")[0], "luc": str(co[0].creation)[:16]}
		if moc and t.la_moi(r, co, tu):
			r["moi"] = 1


@frappe.whitelist()
def da_mo(xem=None):
	"""Nhân viên bán hàng vừa mở một đơn: tắt nhãn Chưa xem cho mọi người. Giám đốc, Kế toán mở xem thì nhãn giữ nguyên,
	vì chưa phải người nhận đơn. Chỉ ghi một dòng View Log, không chạm đơn."""
	_kiem_quyen()
	if not _co_quyen(("Sales User", "Sales Manager")) or _co_quyen(("Giám đốc",)):
		return {"ghi": 0}
	loai, _, ma = str(xem or "").partition(":")
	dt = t.XEM_DT.get(loai)
	if not dt or not ma or not frappe.db.exists(dt, ma):
		frappe.throw("Không tìm thấy đơn này. Tải lại màn Đơn hàng Madeleine rồi mở lại.")
	if not frappe.db.exists("View Log", {"reference_doctype": dt, "reference_name": ma}):
		frappe.get_doc({"doctype": "View Log", "viewed_by": frappe.session.user, "reference_doctype": dt,
			"reference_name": ma}).insert(ignore_permissions=True)
	return {"ghi": 1}


def _gan_khach_cu(rows):
	"""Khách cũ là số điện thoại đã có hoá đơn mua trước ngày lên đơn này (ngày mua lần đầu của hồ sơ CRM, máy tính mỗi đêm,
	gồm cả lịch sử Fabi). Đơn không có số điện thoại thì không ghi gì, màn để ở Chưa rõ."""
	from vagabond.crm import DT_HO_SO
	from vagabond.lib import sdt

	so = {r["khoa"]: sdt(r.get("sdt")) for r in rows}
	ds = sorted(set(so.values()) - {""})
	dau = {}
	if ds:
		dau = {x.sdt: str(x.dau) for x in frappe.db.sql("select sdt, min(lan_dau) dau from `tab%s` where sdt in %%s and la_gop = 0 and lan_dau is not null group by sdt"
			% DT_HO_SO, (tuple(ds),), as_dict=True)}
	t.gan_khach_cu(rows, so, dau)


def _gan_ma_nguon(rows):
	"""Mã riêng của từng nguồn lên mỗi dòng (r["ma_nguon"]), để hiện chip và tìm được trong ô tìm."""
	pid = sorted({r["pancake_id"] for r in rows if r.get("pancake_id")})
	tang = _thu("tang", lambda: {d.don_pancake_id: d.name for d in frappe.get_all("Vagabond Tang Qua VIP",
		filters={"don_pancake_id": ["in", pid]}, fields=["name", "don_pancake_id"], limit_page_length=0, ignore_permissions=True)}, []) if pid else {}
	for r in rows:
		r["ma_nguon"] = t.ma_nguon(r, (tang or {}).get(r.get("pancake_id")) or "")
		r.pop("ma_goc", None)


def _gan_tra_lai(rows):
	"""Khách trả dư (thường là đổi sang tự lấy, bỏ phí giao) mà chưa có phiếu Chuyển lại tiền dư: ghi số phải
	trả lại lên dòng để không ai quên. Có phiếu rồi thì việc nằm ở màn Hoàn tiền của Kế toán."""
	ma = [r["pancake_id"] for r in rows if cua_don.la_ma(r.get("pancake_id")) and r["nhom"] != "huy"]
	if not ma:
		return
	du = {d.name: t.con_tra_lai(d.phai_tra, d.da_tra) for d in frappe.get_all(cua_don.DT, filters={"name": ["in", ma]},
		fields=["name", "phai_tra", "da_tra"], limit_page_length=0)}
	du = {k: v for k, v in du.items() if v}
	if not du:
		return
	from vagabond import hoan_tien

	co = hoan_tien.don_da_co_phieu(list(du))
	for r in rows:
		if du.get(r.get("pancake_id")) and r["pancake_id"] not in co:
			r["tra_lai"] = du[r["pancake_id"]]


def _gan_erp(rows):
	"""v964: số đơn đặt trước ERP và tình trạng YCSX của từng đơn. Hỏng thì màn vẫn chạy như cũ."""
	try:
		from vagabond import don_ve_erp

		return don_ve_erp.gan_vao_dong(rows)
	except Exception:
		frappe.log_error(title="so_don: ghép đơn đặt trước ERP", message=frappe.get_traceback())
		return 0


def _quyen_tkr():
	from vagabond.thiet_ke_rieng import QUYEN_TKR

	return QUYEN_TKR


def _quyen_si():
	from vagabond.banh_si import QUYEN_XEM_SI

	return QUYEN_XEM_SI


@frappe.whitelist(methods=["POST"])
def luu_diem_giao_web(ma=None):
	"""Điểm làm đơn web giao tận nơi. Rỗng là chưa chọn: đơn vào chip Chưa rõ điểm."""
	if not _co_quyen(QUYEN_CAI):
		frappe.throw("Chỉ giám đốc, trưởng Sales và quản trị hệ thống đổi được ô này.", frappe.PermissionError)
	ma = str(ma or "").strip().upper()
	if ma and ma not in {d["ma"] for d in _ds_diem()}:
		frappe.throw("Không có điểm bán mang mã %s. Chọn lại trong danh sách." % ma)
	frappe.db.set_single_value("Vagabond Settings", O_DIEM_GIAO_WEB, ma or KHONG_CHON)
	frappe.db.commit()
	return {"ok": 1, "ma": ma}


# ---------------------------------------------------------------- kéo đơn xa

def khuc_xa(hom_nay):
	"""[(tu, den)] các khúc 7 ngày từ ngày kia tới hết 30 ngày tới. THUẦN theo add_days."""
	ra = []
	a = XA_TU
	while a <= XA_DEN:
		b = min(a + XA_KHUC - 1, XA_DEN)
		ra.append((_ngay(hom_nay, a), _ngay(hom_nay, b)))
		a = b + 1
	return ra


def xoay(ds, luot):
	"""Bắt đầu từ khúc thứ (luot mod số khúc): lượt nào hết giờ giữa chừng thì
	lượt sau bắt đầu ở khúc khác, không khúc nào bị bỏ mãi. THUẦN."""
	ds = list(ds or [])
	if not ds:
		return ds
	i = int(luot or 0) % len(ds)
	return ds[i:] + ds[:i]


def dong_bo_xa():
	"""Lịch 30 phút: kéo đơn Pancake ngày xa về Van Don. Lỗi một khúc không chặn
	khúc khác; khoá chung với nhịp 5 phút bận thì bỏ lượt, lượt sau làm."""
	import time

	from vagabond import van_don

	from frappe.utils import now_datetime

	bat_dau = time.monotonic()
	g = now_datetime()
	for tu, den in xoay(khuc_xa(nowdate()), g.hour * 2 + g.minute // 30):
		# Chạy lúc phút 18 và 48; dừng trước phút 20, 50 để nhịp 5 phút của
		# Vận đơn không gặp khoá bận. Khúc chưa tới lượt chờ 30 phút sau.
		if time.monotonic() - bat_dau > 90:
			return
		try:
			ra = van_don._dong_bo_pancake(tu, den=den)
			if ra.get("loi"):
				frappe.log_error(json.dumps(ra["loi"], ensure_ascii=False)[:5000], "so_don: đơn xa cần đồng bộ lại")
		except Exception as e:
			if "Lock" in type(e).__name__:
				return
			frappe.log_error(frappe.get_traceback(), "so_don: kéo đơn xa %s - %s" % (tu, den))
