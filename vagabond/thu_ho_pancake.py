# -*- coding: utf-8 -*-
"""Quầy thu hộ tiền đơn Sales lên tay trên Pancake: Zalo, Instagram, Facebook (v1010, anh Việt chọn 24/12/2026).

Thẻ Thu tại quầy (thu_ho_quay, v801) ghi khoản thu lên bản ghi đơn web, nên đơn không qua trang web không
có chỗ ghi. Tệp này cho các đơn đó đi cùng màn, cùng luật: khoản thu nằm ở Vagabond Thu Ho Don với đúng
các ô vgb_thq_* của đơn web, và mọi chỗ đọc khoản thu hộ ở thu_ho_quay đọc cả hai bảng.

Số phải thu đọc thẳng từ đơn Pancake lúc bấm. Đo 493 đơn giao 20-26/12/2026: ô `cod` luôn bằng tổng khách
phải trả trừ `prepaid`, và `prepaid` đã gồm các ô tiền từng kênh, nên không cộng hai thứ đó với nhau.

Không ghi sổ và không ghi ngược sang Pancake.
"""

import re

from vagabond import thu_ho_quay as thq
from vagabond.gia_pancake import _so

DT = thq.DT_PC
# Mã đơn trên màn quầy: phân biệt đơn Pancake với mã đơn web (DW-..., WO-...).
DAU = "PC-"
# 4 đang hoàn, 5 đã hoàn, 6 đã huỷ, 7 đã xoá.
DA_HUY = (4, 5, 6, 7)
DA_GIAO = 3


def ma_tu(ma):
	"""PC-100702 thành 100702; không phải đơn Pancake thì rỗng. THUẦN."""
	m = re.fullmatch(r"PC-([0-9A-Z]{3,20})", str(ma or "").strip().upper())
	return m.group(1) if m else ""


def _tu_lay(o):
	return str(o.get("received_at_shop") or "").lower() in ("true", "1")


def tong(o):
	"""Tổng khách phải trả, gồm phí giao thu khách. THUẦN."""
	return _so(o.get("total_price_after_sub_discount"))


def con_lai(o):
	"""Khách còn nợ theo đơn. THUẦN."""
	return max(0.0, _so(o.get("con_thu") if o.get("so_don_erp") else o.get("cod")))


def sales_ghi_tay(o):
	"""Số Sales đã ghi tay là tiền mặt hay cà thẻ mà không có giao dịch nào chứng minh: có thể chính là
	khoản khách trả ở quầy. Tiền mặt của đơn đã giao tận nơi là nhân viên giao hàng thu, không tính. THUẦN."""
	if o.get("so_don_erp"):
		return 0.0
	giao_xong = not _tu_lay(o) and int(_so(o.get("status"))) == DA_GIAO
	return max(0.0, thq.ghi_tay(o) - (max(0.0, _so(o.get("cash"))) if giao_xong else 0.0))


def trang_thai(o, thu):
	"""(trạng thái, số quầy thu được). `thu` là bản ghi Vagabond Thu Ho Don hoặc rỗng. THUẦN."""
	if int(_so(o.get("status"))) in DA_HUY:
		return thq.TT_HUY, 0.0
	if _so(thq._lay(thu, thq.O_SO)) > 0.5:
		return thq.TT_QUAY, 0.0
	con = con_lai(o)
	if con >= thq.TIEN_TOI_THIEU:
		return (thq.TT_THIEU if _so(o.get("prepaid")) > 0 else thq.TT_CHUA), con
	tay = sales_ghi_tay(o)
	if tay >= thq.TIEN_TOI_THIEU:
		return thq.TT_SALES, tay
	return thq.TT_ONLINE, 0.0


def pt_hoa_don(thu, tong_nay=0):
	"""(phương thức, mã) cho hoá đơn Sales; None khi quầy chưa thu. Quầy chỉ thu một phần của đơn (khách
	cọc trước, hay đơn tăng tiền sau khi thu) thì để Sales chọn. `tong_nay`: tổng đơn hiện tại. THUẦN."""
	so = _so(thq._lay(thu, thq.O_SO))
	if so <= 0.5:
		return None
	if so + 0.5 < max(_so(thq._lay(thu, "tong")), _so(tong_nay)):
		return "", ""
	return str(thq._lay(thu, thq.O_PT) or ""), str(thq._lay(thu, thq.O_MA) or "")


def the_don(o, thu, luc, nhan, mon, anh=None):
	"""Một dòng màn Thu tại quầy, cùng khuôn thu_ho_quay.the_don. `luc`, `nhan` là giờ Việt Nam. THUẦN."""
	tt, con = trang_thai(o, thu)
	sa = o.get("shipping_address") or {}
	lay = thq._lay
	pid = str(o.get("id") or "")
	ten = (o.get("bill_full_name") or sa.get("full_name") or "").strip()
	nguoi_nhan = (sa.get("full_name") or "").strip()
	return {
		"ma": DAU + pid, "pc": pid, "tt": tt, "tt_chu": thq.NHAN_TT[tt], "sales": 1,
		"luc": str(luc or "")[:16], "nhan": str(nhan or "")[:16],
		"ten": ten or "Khách lẻ", "sdt": (o.get("bill_phone_number") or sa.get("phone_number") or "").strip(),
		"nguoi_nhan": nguoi_nhan if nguoi_nhan != ten else "",
		"tu_lay": 1 if _tu_lay(o) else 0,
		"noi": "" if _tu_lay(o) else (sa.get("full_address") or sa.get("address") or "").strip(),
		"mon": [{"ten": m.get("ten") or m.get("ma_hang"), "sl": int(_so(m.get("so_luong"))), "anh": (anh or {}).get(m.get("ma_hang")) or ""}
			for m in mon or [] if int(_so(m.get("so_luong"))) > 0],
		"tong": int(round(tong(o))), "phi_sau": 0, "giam": 0, "da_online": int(round(_so(o.get("prepaid")))),
		"cach_chon": str(o.get("order_sources_name") or "").strip(), "con": int(round(con)),
		"quay": lay(thu, thq.O_QUAY) or "", "pt": lay(thu, thq.O_PT) or "", "so": int(_so(lay(thu, thq.O_SO))),
		"thu_luc": str(lay(thu, thq.O_LUC) or "")[:16], "ma_the": lay(thu, thq.O_MA) or "",
	}


# ------------------------------------------------------------ chạm Frappe

import frappe  # noqa: E402

F_DOC = ["name", "pancake_id", "tong"] + list(thq.O_THU) + [thq.O_NK]


def _khoa():
	from vagabond.lib import cfg, key

	c = cfg()
	return c, key(c, "pancake_api_key")


def _doc_don(pid):
	"""Đơn ngay lúc này. Đọc hỏng thì chặn thu: thu theo số cũ là thu sai tiền khách."""
	from vagabond.thanh_toan_web import _doc_don_pancake

	c, k = _khoa()
	try:
		o = _doc_don_pancake(c, k, pid)
	except Exception as e:
		frappe.log_error(title="thu_ho_pancake: đọc đơn %s" % pid, message=str(e).replace(k or "\0", "***"))
		frappe.throw("Chưa đọc được đơn %s trên Pancake. Chờ một phút rồi bấm Tải lại." % pid)
	if str((o or {}).get("id") or "").upper() != pid:
		frappe.throw("Không tìm thấy đơn %s." % pid)
	return o


def don_web_cua(pid):
	"""Đơn này có bản ghi đơn web thì khoản thu nằm ở đó, không ghi hai nơi."""
	return frappe.db.get_value(thq.DT, {"pancake_id": pid}, "name") or frappe.db.get_value(thq.DT, {"pancake_display_id": pid}, "name")


def _khoang(khoang):
	"""(ô ngày của Pancake, mốc đầu, mốc cuối) theo chip khoảng ngày."""
	import time

	from frappe.utils import add_days, nowdate

	from vagabond.kiem_banh import _khoang_unix

	if khoang in ("nhan0", "nhan7"):
		return "estimate_delivery_date", _khoang_unix(nowdate())[0], _khoang_unix(add_days(nowdate(), 7 if khoang == "nhan7" else 0))[1]
	nay = int(time.time())
	return "inserted_at", nay - 86400, nay


def _gio_vn(v):
	from vagabond.ngay_pancake import unix_tu_iso
	from vagabond.so_don_erp_thuan import tu_unix_vn

	giay = unix_tu_iso(v) if v else None
	return tu_unix_vn(giay) if giay else ""


def dong_man(khoang, ma="", cong_ty=None):
	"""(các dòng, câu lỗi) đơn Pancake không qua trang web. `ma`: đúng một đơn, mọi ngày. Pancake hỏng thì
	màn vẫn có đơn web, kèm câu báo thiếu."""
	from vagabond.van_don import _mon_tu_pancake

	if cong_ty is not None:
		return _dong_man_doc(khoang, ma, cong_ty)
	c, k = _khoa()
	try:
		if ma:
			from vagabond.thanh_toan_web import _doc_don_pancake

			o = _doc_don_pancake(c, k, ma)
			ds = [o] if str(o.get("id") or "").upper() == ma else []
		else:
			from vagabond.kiem_banh import _keo_don

			ds = _keo_don(c, k, *_khoang(khoang))
	except Exception as e:
		frappe.log_error(title="thu_ho_pancake: danh sách", message=str(e).replace(k or "\0", "***"))
		return [], ("Không tìm thấy đơn %s trên Pancake." % ma) if ma else "Pancake chưa trả dữ liệu, màn chỉ có đơn web. Bấm Tải lại sau một phút."
	theo = {str(o.get("id")).upper(): o for o in ds if o.get("id")}
	if not theo:
		return [], ""
	cac = sorted(theo)
	for r in frappe.get_all(thq.DT, or_filters={"pancake_id": ["in", cac], "pancake_display_id": ["in", cac]},
			fields=["pancake_id", "pancake_display_id"], limit_page_length=0):
		theo.pop(str(r.get("pancake_id") or ""), None)
		theo.pop(str(r.get("pancake_display_id") or ""), None)
	thu_cua = {r["pancake_id"]: r for r in frappe.get_all(DT, filters={"pancake_id": ["in", cac]}, fields=F_DOC, limit_page_length=0)}
	mon = {p: _mon_tu_pancake(o) for p, o in theo.items()}
	anh = thq._anh_mon({m["ma_hang"] for ds_mon in mon.values() for m in ds_mon if m.get("ma_hang")})
	ra = [the_don(o, thu_cua.get(p), _gio_vn(o.get("inserted_at")), _gio_vn(o.get("estimate_delivery_date")), mon[p], anh)
		for p, o in theo.items()]
	return sorted(ra, key=lambda x: x["luc"], reverse=True), ""


def _dong_khoa(pid, o):
	"""Bản ghi khoản thu của đơn, đã khoá hàng. Hai quầy bấm cùng lúc: người sau chờ ở đây rồi thấy
	khoản người trước vừa ghi."""
	if not frappe.db.exists(DT, pid):
		sa = o.get("shipping_address") or {}
		d = frappe.get_doc({"doctype": DT, "pancake_id": pid, "ten_khach": str(o.get("bill_full_name") or sa.get("full_name") or "")[:140]})
		d.flags.qua_man_thu = True
		frappe.db.savepoint("thu_ho_don")
		try:
			d.insert(ignore_permissions=True)
		except frappe.DuplicateEntryError:
			frappe.db.rollback(save_point="thu_ho_don")
			frappe.clear_messages()
	return frappe.db.get_value(DT, pid, F_DOC, as_dict=True, for_update=True)


def thu(pid, quay, pt, so, ma_the):
	"""Quầy đã qua các bước kiểm quyền, điểm bán, ca mở ở thu_ho_quay.thu."""
	from frappe.utils import now_datetime

	o = _doc_don(pid)
	r = _dong_khoa(pid, o)
	tt, con = trang_thai(o, r)
	loi = thq.loi_chung(dict(r, name=pid), tt, con, pt, thq._ds_pt(), so, ma_the,
		thq._hd_da_ghi_so({"pancake_id": pid}))
	if loi:
		frappe.throw(loi)
	o_ghi = thq.gia_tri_thu(quay, pt, con, ma_the, frappe.session.user, now_datetime(), r.get(thq.O_NK))
	# Khoản Sales đã ghi mà quầy đang xác nhận thì chính là tiền quầy cầm; phần ghi tay còn lại là cọc cũ.
	tay_truoc = max(0.0, thq.ghi_tay(o) - (con if tt == thq.TT_SALES else 0.0))
	frappe.db.set_value(DT, pid, dict(o_ghi, tong=tong(o), tay_truoc=tay_truoc))
	thq._bao_sales(pid, {"pancake_display_id": pid}, quay, pt, con, dt=DT)
	frappe.db.commit()
	return {"ok": 1, "ma": DAU + pid, "so": con, "pt": pt, "quay": quay}


def cho_hoa_don(pid, did, tong_nay=0):
	"""(phương thức, mã) của khoản quầy đã thu cho hoá đơn Pancake; None khi quầy chưa thu."""
	ma = [str(x).strip().upper() for x in (pid, did) if str(x or "").strip()]
	if not ma:
		return None
	r = frappe.db.get_value(DT, {"pancake_id": ["in", ma], thq.O_SO: [">", 0]}, F_DOC, as_dict=True)
	return pt_hoa_don(r, tong_nay) if r else None



def _dong_man_doc(khoang, ma, cong_ty):
	"""Chỉ đọc bản đơn ERP đã có căn cứ công ty; không kéo hoặc ghi bù nguồn ngoài."""
	from vagabond import cua_don
	from vagabond.ngay_pancake import unix_tu_iso
	from vagabond.van_don import _mon_tu_pancake
	pids = [r[0] for r in frappe.db.sql("""select distinct i.custom_pancake_id from `tabSales Invoice` i
		where i.company=%s and ifnull(i.custom_pancake_id,'')!='' and not exists
		(select 1 from `tabSales Invoice` x where x.custom_pancake_id=i.custom_pancake_id and ifnull(x.company,'')!=i.company)""", (cong_ty,))]
	if ma:
		pids = [p for p in pids if p == ma]
	web = frappe.get_all(thq.DT, or_filters={"pancake_id": ["in", pids or ["-"]], "pancake_display_id": ["in", pids or ["-"]]}, fields=["pancake_id", "pancake_display_id"], limit_page_length=0)
	co_web = {str(r.get(k) or "") for r in web for k in ("pancake_id", "pancake_display_id")}
	ra = []
	for p in pids:
		if p in co_web or not cua_don.la_ma(p):
			continue
		o = cua_don.doc(p)
		if not o:
			continue
		if not ma:
			cot, tu, den = _khoang(khoang)
			luc = unix_tu_iso(o.get(cot))
			if luc is None or not tu <= luc <= den:
				continue
		thu = frappe.db.get_value(DT, {"pancake_id": p}, F_DOC, as_dict=True) or {}
		mon = _mon_tu_pancake(o)
		ra.append(the_don(o, thu, _gio_vn(o.get("inserted_at")), _gio_vn(o.get("estimate_delivery_date")), mon))
	return ra, "Chỉ gồm đơn đã lưu trong hệ thống và có chứng từ cùng công ty."
